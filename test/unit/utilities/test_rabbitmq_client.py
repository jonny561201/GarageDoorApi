import pytest
from mock import MagicMock, patch

from svc.constants.home_automation import Garage
from svc.utilities.rabbitmq_client import RabbitMQClient


@patch('svc.utilities.rabbitmq_client.time')
@patch('svc.utilities.rabbitmq_client.pika')
class TestRabbitMQClientConsume:
    WORKER = MagicMock()

    def setup_method(self):
        self.CLIENT = RabbitMQClient(MagicMock())

    def __arrange(self, mock_time, loops):
        mock_time.sleep.side_effect = [None] * (loops - 1) + [StopIteration()]

    def test_consume__should_declare_queue_before_consuming(self, mock_pika, mock_time):
        self.__arrange(mock_time, 1)
        channel = mock_pika.BlockingConnection.return_value.channel.return_value

        with pytest.raises(StopIteration):
            self.CLIENT._consume(self.WORKER)

        channel.queue_declare.assert_called_once_with(queue=Garage.QUEUE, durable=True)
        channel.basic_consume.assert_called_once_with(queue=Garage.QUEUE, on_message_callback=self.WORKER, auto_ack=False)
        channel.start_consuming.assert_called_once()

    def test_consume__should_retry_after_broker_unavailable(self, mock_pika, mock_time):
        self.__arrange(mock_time, 2)
        mock_pika.BlockingConnection.side_effect = [Exception('refused'), MagicMock()]

        with pytest.raises(StopIteration):
            self.CLIENT._consume(self.WORKER)

        assert mock_pika.BlockingConnection.call_count == 2

    def test_consume__should_wait_between_reconnect_attempts(self, mock_pika, mock_time):
        self.__arrange(mock_time, 1)
        mock_pika.BlockingConnection.side_effect = Exception('refused')

        with pytest.raises(StopIteration):
            self.CLIENT._consume(self.WORKER)

        mock_time.sleep.assert_called_once_with(Garage.RECONNECT_SECONDS)

    def test_consume__should_close_open_connection_after_consuming_stops(self, mock_pika, mock_time):
        self.__arrange(mock_time, 1)
        connection = mock_pika.BlockingConnection.return_value
        connection.is_open = True

        with pytest.raises(StopIteration):
            self.CLIENT._consume(self.WORKER)

        connection.close.assert_called_once()


@patch('svc.utilities.rabbitmq_client.threading.Thread')
def test_start_consumer__should_start_daemon_thread_with_worker(mock_thread):
    client = RabbitMQClient(MagicMock())
    worker = MagicMock()

    client.start_consumer(worker)

    mock_thread.assert_called_once_with(target=client._consume, args=(worker,), daemon=True)
    mock_thread.return_value.start.assert_called_once()
